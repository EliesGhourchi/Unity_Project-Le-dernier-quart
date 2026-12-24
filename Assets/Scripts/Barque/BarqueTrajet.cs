using System.Collections;
using System.Collections.Generic;
using Unity.VisualScripting;
using UnityEngine;
using UnityEngine.Events;
public class BarqueTrajet : MonoBehaviour
{
    [Header("Parametres bateau")]
    [SerializeField] private bool BarqueEnMarche=false;
    [SerializeField] private float vitesseMax=5.0f;
    [SerializeField] private float vitesse=0.0f;
    [SerializeField] private float vitesseAcceleration=1.0f;
    [SerializeField] private float vitesseRotation=45.0f;

    [SerializeField] private Rigidbody rb;
    
    [SerializeField] private Transform Player;
    [SerializeField] private UnityEvent onAmmare;
    [SerializeField] private Transform[] pointsTrajet;
    private Vector3 tronconArrivee;
    private Vector3 tronconDepart;
    private int indexPoint=0;

    [Header("Moteur")]
    [SerializeField] private AudioSource sourceMoteur;
    [SerializeField] private Transform moteur;
    [SerializeField] private Quaternion reposMoteur;

    public void LancerTrajet(){
        if (BarqueEnMarche || indexPoint == pointsTrajet.Length - 1) return;
        BarqueEnMarche=true;
        sourceMoteur.Play();
    }
    public void Ammare(){
        BarqueEnMarche=false;
        vitesse=0;
        Player.SetParent(null);
        onAmmare.Invoke();
        sourceMoteur.Stop();
    }

    // Start is called before the first frame update
    void Start()
    {
        rb=GetComponent<Rigidbody>();
        reposMoteur = moteur.localRotation;
    }

    // Update is called once per frame
    void FixedUpdate()
    {
        float rayonVirage = 10f;
        float d = 10f;
        sourceMoteur.pitch = 0.8f + 0.5f * vitesse / vitesseMax;

        if (!BarqueEnMarche) return;
        moteur.localRotation = reposMoteur * Quaternion.Euler(0, 0, Mathf.Sin(Time.time * 60f) * 0.7f);
        float distance = Vector3.Distance(rb.position, pointsTrajet[indexPoint].position);
        rayonVirage=vitesse/(vitesseRotation*Mathf.Deg2Rad);

        if(distance <= ((vitesse*vitesse)/(2*vitesseAcceleration)) && indexPoint == pointsTrajet.Length - 1){
            vitesse-=vitesseAcceleration*Time.deltaTime; // decceleration
            vitesse=Mathf.Max(vitesse, 0.3f);      // minimum vitesse
        }else{
            vitesse+=vitesseAcceleration*Time.deltaTime; // acceleration
            vitesse=Mathf.Min(vitesse, vitesseMax);      // maximum vitesse
        }
        if (indexPoint == pointsTrajet.Length - 1){      // si c'est le dernier point
            if (distance <= 0.05f){
                Ammare();
                return;
            }
        }else{                                           // sinon (point intermédiaire)
            if (indexPoint >= 1 && indexPoint<=pointsTrajet.Length - 1)
            {
                tronconArrivee= pointsTrajet[indexPoint].position - pointsTrajet[indexPoint-1].position;
                tronconDepart= pointsTrajet[indexPoint+1].position - pointsTrajet[indexPoint].position;
                d=rayonVirage*Mathf.Tan((Vector3.Angle(tronconDepart, tronconArrivee)/2)* Mathf.Deg2Rad);
                d=Mathf.Max(d, 1f);
            }
            if (distance <= d*1.2f){               //assez près
                indexPoint++;
            }
        }
        if(indexPoint==pointsTrajet.Length - 1){
             rb.MovePosition(Vector3.MoveTowards(rb.position,pointsTrajet[indexPoint].position, vitesse*Time.deltaTime));
        }else{
                   rb.MovePosition(rb.position + rb.rotation * Vector3.forward * vitesse * Time.deltaTime);
        }
        Vector3 direction = pointsTrajet[indexPoint].position - rb.position;   // arrivée - départ
        direction.y = 0;                            // la barque reste à plat
        if (direction != Vector3.zero){
            Quaternion rotationCible = Quaternion.LookRotation(direction);
            rb.MoveRotation(Quaternion.RotateTowards(rb.rotation, rotationCible, vitesseRotation * Time.deltaTime));
        }


    }
}