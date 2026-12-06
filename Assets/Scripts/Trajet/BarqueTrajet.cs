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

    [SerializeField] private Transform Quai;
    [SerializeField] private Transform Player;
    [SerializeField] private UnityEvent onAmmare;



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
        Invoke("LancerTrajet",3f); //lance apres 3s LancerTrajet
    }

    // Update is called once per frame
    void Update()
    {
        if (!BarqueEnMarche) return;
        float distance = Vector3.Distance(transform.position, Quai.position);
        if(BarqueEnMarche && distance >= 12.5f){
            vitesse+=vitesseAcceleration*Time.deltaTime; // acceleration
            vitesse=Mathf.Min(vitesse, vitesseMax);      // max vitesseMax

        }else{
            vitesse-=vitesseAcceleration*Time.deltaTime; // acceleration
            vitesse=Mathf.Max(vitesse, 0.3f);      // max vitesseM
        }
        if (distance <= 0.05f){
                Ammare();
        }
        transform.position=Vector3.MoveTowards(transform.position,Quai.position, vitesse*Time.deltaTime);
    }
}
