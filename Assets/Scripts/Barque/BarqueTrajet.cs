using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
public class BarqueTrajet : MonoBehaviour
{
    [SerializeField] private bool BarqueEnMarche=false;
    [SerializeField] private float vitesseMax=5.0f;
    [SerializeField] private float vitesse=0.0f;
    [SerializeField] private float vitesseAcceleration=1.0f;
    [SerializeField] private float vitesseRotation=45.0f;
    private Vector3 tronconArrivee;
    private Vector3 tronconDepart;
    
    [SerializeField] private Transform Player;
    [SerializeField] private UnityEvent onAmmare;
    [SerializeField] private Transform[] pointsTrajet;
    private int indexPoint=0;


    public void LancerTrajet(){
        BarqueEnMarche=true;
    }
    public void Ammare(){
        BarqueEnMarche=false;
        vitesse=0;
        Player.SetParent(null);
        onAmmare.Invoke();

    }

    // Start is called before the first frame update
    void Start()
    {
        
    }

    // Update is called once per frame
    void Update()
    {
        float rayonVirage = 10f;
        float d = 10f;

        if (!BarqueEnMarche) return;
        float distance = Vector3.Distance(transform.position, pointsTrajet[indexPoint].position);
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
            if (distance <= d*1.2f){               //     et qu'on est assez près
                indexPoint++;
            }
        }
        if(indexPoint==pointsTrajet.Length - 1){
             transform.position=Vector3.MoveTowards(transform.position,pointsTrajet[indexPoint].position, vitesse*Time.deltaTime);
        }else{
                    transform.position+=transform.forward*vitesse*Time.deltaTime;
        }
        Vector3 direction = pointsTrajet[indexPoint].position - transform.position;   // arrivée - départ
        direction.y = 0;                            // la barque reste à plat
        if (direction != Vector3.zero){
            Quaternion rotationCible = Quaternion.LookRotation(direction);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, rotationCible, vitesseRotation * Time.deltaTime);
        }


    }
}