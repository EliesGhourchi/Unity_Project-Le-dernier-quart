using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class BarqueTrajet : MonoBehaviour
{
    [SerializeField] private bool BarqueEnMarche=false;
    [SerializeField] private float vitesseMax=5.0f;
    [SerializeField] private float vitesse=0.0f;
    [SerializeField] private float vitesseAcceleration=1.0f;

    [SerializeField] private Transform Quai;
    [SerializeField] private Transform Player;


    public void LancerTrajet(){
        BarqueEnMarche=true;
    }
    public void Ammare(){
        BarqueEnMarche=false;
        vitesse=0;
    }

    // Start is called before the first frame update
    void Start()
    {
        Invoke("LancerTrajet",3f); //lance apres 3s LancerTrajet
    }

    // Update is called once per frame
    void Update()
    {
        if(BarqueEnMarche){
            vitesse+=vitesseAcceleration*Time.deltaTime; // acceleration
            vitesse=Mathf.Min(vitesse, vitesseMax);      // max vitesseMax
            transform.position=Vector3.MoveTowards(transform.position,Quai.position, vitesse*Time.deltaTime);
        }
        if (Vector3.Distance <= 3)
        {
            vitesse+=vitesseAcceleration*Time.deltaTime; // acceleration
            vitesse=Mathf.max(vitesse, 0f);      // max vitesseMax
            transform.position=Vector3.MoveTowards(transform.position,Quai.position, vitesse*Time.deltaTime);
            if (BarqueEnMarche && Vector3.Distance <= 0.1f)
            {
                Ammare();
            }

        }
    }
}
